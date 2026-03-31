from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from .models import Player, Session, PlayerSessionStats, RATE_CHOICES


def home(request):
    return redirect('poker:session_list')


def player_list(request):
    players = Player.objects.all().order_by('name')
    return render(request, 'poker/player_list.html', {'players': players})


def player_add(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        next_url = request.POST.get('next') or request.GET.get('next')
        if name:
            player, _ = Player.objects.get_or_create(name=name)
            # If redirecting back to a session, auto-add the player to it
            if next_url:
                import re
                match = re.search(r'/sessions/(\d+)/', next_url)
                if match:
                    session = Session.objects.filter(pk=match.group(1)).first()
                    if session:
                        PlayerSessionStats.objects.get_or_create(player=player, session=session)
        if next_url:
            return redirect(next_url)
        return redirect('poker:player_list')
    return render(request, 'poker/player_list.html', {
        'players': Player.objects.all().order_by('name'),
    })


def player_delete(request, pk):
    player = get_object_or_404(Player, pk=pk)
    if request.method == 'POST':
        player.delete()
    return redirect('poker:player_list')


def session_list(request):
    sessions = Session.objects.prefetch_related('stats').all()
    return render(request, 'poker/session_list.html', {'sessions': sessions})


def session_add(request):
    if request.method == 'POST':
        date = request.POST.get('date')
        if date:
            session = Session.objects.create(date=date)
            player_ids = request.POST.getlist('player_ids')
            for pid in player_ids:
                player = Player.objects.filter(pk=pid).first()
                if player:
                    PlayerSessionStats.objects.get_or_create(player=player, session=session)
            return redirect('poker:session_detail', pk=session.pk)
    players = Player.objects.all().order_by('name')
    return render(request, 'poker/session_add.html', {'players': players})


def session_detail(request, pk):
    session = get_object_or_404(Session, pk=pk)
    stats = session.stats.select_related('player').order_by('player__name')
    available_players = Player.objects.exclude(
        pk__in=stats.values_list('player_id', flat=True)
    ).order_by('name')
    net_total = sum(s.total for s in stats)
    return render(request, 'poker/session_detail.html', {
        'session': session,
        'stats': stats,
        'available_players': available_players,
        'net_total': net_total,
        'rates': RATE_CHOICES,
    })


def session_delete(request, pk):
    session = get_object_or_404(Session, pk=pk)
    if request.method == 'POST':
        session.delete()
    return redirect('poker:session_list')


def session_add_players(request, session_pk):
    session = get_object_or_404(Session, pk=session_pk)
    if request.method == 'POST':
        player_ids = request.POST.getlist('player_ids')
        for pid in player_ids:
            player = get_object_or_404(Player, pk=pid)
            PlayerSessionStats.objects.get_or_create(player=player, session=session)
    return redirect('poker:session_detail', pk=session.pk)


def stats_increment(request, pk):
    stat = get_object_or_404(PlayerSessionStats, pk=pk)
    if request.method == 'POST':
        rate = request.POST.get('rate', '50')
        delta = request.POST.get('delta', '1')
        field = f'hands_{rate}'
        if hasattr(stat, field):
            try:
                current = getattr(stat, field)
                setattr(stat, field, current + int(delta))
                stat.save()
            except (ValueError, TypeError):
                pass
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            session = stat.session
            all_stats = session.stats.all()
            net_total = sum(s.total for s in all_stats)
            hands_data = {f'hands_{r}': getattr(stat, f'hands_{r}') for r in RATE_CHOICES}
            return JsonResponse({
                'total': stat.total,
                'net_total': net_total,
                'is_balanced': net_total == 0,
                **hands_data,
            })
    return redirect('poker:session_detail', pk=stat.session.pk)


def stats_delete(request, pk):
    stat = get_object_or_404(PlayerSessionStats, pk=pk)
    session_pk = stat.session.pk
    if request.method == 'POST':
        stat.delete()
    return redirect('poker:session_detail', pk=session_pk)


def stats_overview(request):
    players = Player.objects.all().order_by('name')
    player_stats = []
    for player in players:
        entries = PlayerSessionStats.objects.filter(player=player).select_related('session')
        total_amount = sum(e.total for e in entries)
        player_stats.append({
            'player': player,
            'total_amount': total_amount,
            'sessions_played': entries.count(),
        })
    player_stats.sort(key=lambda x: x['total_amount'], reverse=True)
    return render(request, 'poker/stats_overview.html', {'player_stats': player_stats})
