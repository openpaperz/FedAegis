x = 10:10:200;
my = [2.03, 1.79, 1.68, 1.59, 1.54, 1.49, 1.45, 1.43, 1.41, 1.39, 1.36, 1.35, 1.33, 1.32, 1.30, 1.29, 1.27, 1.27, 1.24, 1.24];
krum = [2.04, 1.82, 1.72, 1.60, 1.55, 1.51, 1.48, 1.46, 1.43, 1.41, 1.40, 1.37, 1.36, 1.35, 1.33, 1.32, 1.32, 1.31, 1.30, 1.31];
user = [2.24, 2.11, 2.00, 1.90, 1.84, 1.81, 1.75, 1.71, 1.68, 1.65, 1.61, 1.60, 1.58, 1.56, 1.54, 1.52, 1.50, 1.50, 1.49, 1.48];
avg = [2.24, 2.12, 2.01, 1.91, 1.85, 1.83, 1.77, 1.73, 1.69, 1.66, 1.62, 1.61, 1.58, 1.57, 1.55, 1.53, 1.52, 1.52, 1.51, 1.49];

colors = [
0  114  189;
237  177   32;
119  172   48;
217   83   25;];
colors = colors/255;
mc = colors(4, :); % myagg
kc = colors(3, :); % krum
uc = colors(2, :); % udp
ac = colors(1, :); % avg

% mc = [62, 107, 7] / 255;
% kc = [237, 177, 32] / 255;
% uc = [126, 47, 142] / 255;
% ac = [217, 83, 25] / 255;
% Create a new figure.
% figure;

% Set the figure aspect ratio, for example 16:9.
desiredAspectRatio = 7.7/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

% Plot four lines, set their colors, styles, and widths, and add labels.
plot(x, my, '-', 'Marker', '^', 'Color', mc, 'LineWidth', 1.5, 'DisplayName', 'FedAegis');
hold on; % Keep the current plot to add more lines.

plot(x, krum, '-.', 'Marker', 'v', 'Color', kc, 'LineWidth', 1.5, 'DisplayName', 'Multi-Krum');
plot(x, user, ':', 'Marker', 'o', 'Color', uc, 'LineWidth', 1.5, 'DisplayName', 'UDP-FL');
plot(x, avg, '--', 'Marker', 's', 'Color', ac, 'LineWidth', 1.5, 'DisplayName', 'FedAvg');

legend('Location', 'northeast', 'FontWeight', 'bold');

set(gca, 'FontSize', 28, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Training Loss', 'FontWeight', 'bold');
xlim([22, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([1.2, 2.2]); % Set the axis limits.
yticks(1.2:0.2:2.2); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/cifar10_base_train_loss.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
